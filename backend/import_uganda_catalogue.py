
from sqlalchemy import select

from app.core.database import SessionLocal
from app.models import Destination, Experience


DESTINATIONS = [
    {
        "name": "Bwindi Impenetrable National Park",
        "slug": "bwindi-impenetrable-national-park",
        "description": (
            "A protected rainforest in southwestern Uganda, known for its "
            "mountain gorillas, rich biodiversity and forest landscapes. "
            "Visitors can explore gorilla trekking, birdwatching and "
            "cultural experiences associated with communities around the forest."
        ),
        "title": "Mountain Gorilla Trekking",
        "experience_slug": "mountain-gorilla-trekking-bwindi",
        "summary": "Discover Bwindi's rainforest through a guided mountain gorilla trekking experience.",
    },
    {
        "name": "Murchison Falls National Park",
        "slug": "murchison-falls-national-park",
        "description": (
            "Uganda's largest national park, where the Nile passes through "
            "a narrow gorge and plunges over Murchison Falls. The park offers "
            "river excursions, hiking and wildlife viewing across its savanna landscapes."
        ),
        "title": "Discover Murchison Falls",
        "experience_slug": "discover-murchison-falls",
        "summary": "Explore the dramatic waterfall and surrounding Nile landscape.",
    },
    {
        "name": "Queen Elizabeth National Park",
        "slug": "queen-elizabeth-national-park",
        "description": (
            "A diverse protected area in western Uganda, known for its savanna, "
            "wetlands, crater lakes and wildlife. Visitors can explore the "
            "Kazinga Channel, Ishasha sector and Kyambura Gorge."
        ),
        "title": "Cruise the Kazinga Channel",
        "experience_slug": "kazinga-channel-cruise",
        "summary": "Explore the Kazinga Channel by boat and discover its wetland environment.",
    },
    {
        "name": "Kidepo Valley National Park",
        "slug": "kidepo-valley-national-park",
        "description": (
            "A remote national park in northeastern Uganda, characterised by "
            "open valleys, rugged mountain scenery and savanna habitats."
        ),
        "title": "Explore Kidepo Valley",
        "experience_slug": "explore-kidepo-valley",
        "summary": "Discover Kidepo's open landscapes and wildlife through a park exploration.",
    },
    {
        "name": "Kibale Forest National Park",
        "slug": "kibale-forest-national-park",
        "description": (
            "A tropical forest in western Uganda recognised for its chimpanzee "
            "population and primate diversity. Visitors can take part in "
            "chimpanzee tracking and explore nearby wetland habitats."
        ),
        "title": "Chimpanzee Tracking",
        "experience_slug": "chimpanzee-tracking-kibale",
        "summary": "Explore Kibale Forest on a guided chimpanzee tracking experience.",
    },
    {
        "name": "Lake Mburo National Park",
        "slug": "lake-mburo-national-park",
        "description": (
            "A protected landscape of rolling hills, acacia woodland, grassland "
            "and lakes in western Uganda. Activities include walking safaris, "
            "horseback excursions, game drives and boat trips."
        ),
        "title": "Explore Lake Mburo",
        "experience_slug": "explore-lake-mburo",
        "summary": "Discover Lake Mburo's landscapes through walking, horseback or water-based activities.",
    },
    {
        "name": "Mgahinga Gorilla National Park",
        "slug": "mgahinga-gorilla-national-park",
        "description": (
            "A mountainous national park in southwestern Uganda, within the "
            "Virunga region. Experiences include gorilla trekking, golden "
            "monkey tracking, volcano hikes and the Batwa cultural trail."
        ),
        "title": "Explore the Virunga Slopes",
        "experience_slug": "explore-virunga-slopes",
        "summary": "Discover Mgahinga's volcanic landscapes, forest habitats and nature experiences.",
    },
    {
        "name": "Rwenzori Mountains",
        "slug": "rwenzori-mountains",
        "description": (
            "A mountain range in western Uganda known for its high peaks, "
            "distinct vegetation zones and alpine landscapes. Visitors can "
            "choose from lower-altitude hikes to longer trekking expeditions."
        ),
        "title": "Trek the Mountains of the Moon",
        "experience_slug": "trek-mountains-of-the-moon",
        "summary": "Explore the Rwenzori mountain environment through guided hiking and trekking.",
    },
    {
        "name": "Mount Elgon National Park",
        "slug": "mount-elgon-national-park",
        "description": (
            "A volcanic mountain landscape in eastern Uganda, featuring hiking "
            "routes, forest habitats, caves and the nearby Sipi Falls area."
        ),
        "title": "Discover Sipi Falls",
        "experience_slug": "discover-sipi-falls",
        "summary": "Explore the Sipi Falls area and the surrounding Mount Elgon landscape.",
    },
    {
        "name": "Semuliki National Park",
        "slug": "semuliki-national-park",
        "description": (
            "A lowland tropical forest landscape in western Uganda, associated "
            "with the Congo Basin ecosystem. Visitors can explore forest trails, "
            "birdwatching areas and the Sempaya hot springs."
        ),
        "title": "Visit the Sempaya Hot Springs",
        "experience_slug": "sempaya-hot-springs",
        "summary": "Discover the Sempaya hot springs and the surrounding Semuliki forest.",
    },
    {
        "name": "Ssese Islands, Lake Victoria",
        "slug": "ssese-islands-lake-victoria",
        "description": (
            "An archipelago in Lake Victoria offering island landscapes, beaches, "
            "fishing communities and opportunities for boat excursions, fishing "
            "and nature walks."
        ),
        "title": "Explore the Ssese Islands",
        "experience_slug": "explore-ssese-islands",
        "summary": "Discover Lake Victoria's islands through boat excursions and nature walks.",
    },
    {
        "name": "Lake Bunyonyi",
        "slug": "lake-bunyonyi",
        "description": (
            "A scenic lake in southwestern Uganda, surrounded by terraced hills "
            "and dotted with islands. Visitors can explore the area through "
            "canoeing, boat excursions and visits to nearby communities."
        ),
        "title": "Explore Lake Bunyonyi",
        "experience_slug": "explore-lake-bunyonyi",
        "summary": "Discover Lake Bunyonyi's islands and surrounding hills through canoeing and excursions.",
    },
    {
        "name": "Source of the Nile, Jinja",
        "slug": "source-of-the-nile-jinja",
        "description": (
            "A well-known attraction in Jinja associated with the outflow of "
            "the Nile from Lake Victoria. Visitors can take boat excursions "
            "and explore nearby adventure activities."
        ),
        "title": "Visit the Source of the Nile",
        "experience_slug": "visit-source-of-the-nile",
        "summary": "Explore the Source of the Nile area through a boat excursion and a visit to its surroundings.",
    },
    {
        "name": "Bujagali Falls",
        "slug": "bujagali-falls",
        "description": (
            "An area along the Nile near Jinja associated with river scenery "
            "and adventure tourism. Activities in the wider area include "
            "rafting and kayaking, subject to local operators and conditions."
        ),
        "title": "Experience the Nile Rapids",
        "experience_slug": "experience-nile-rapids",
        "summary": "Discover Nile adventure activities around Jinja with a qualified local operator.",
    },
    {
        "name": "Kasubi Tombs",
        "slug": "kasubi-tombs",
        "description": (
            "A cultural and historical site in Kampala serving as the burial "
            "ground of Buganda kings. The site is recognised for its cultural "
            "significance and traditional architecture."
        ),
        "title": "Discover Buganda's Royal Heritage",
        "experience_slug": "buganda-royal-heritage",
        "summary": "Learn about Buganda's royal history and cultural heritage through a visit to the Kasubi Tombs.",
    },
    {
        "name": "Sezibwa Falls",
        "slug": "sezibwa-falls",
        "description": (
            "A waterfall and cultural site in central Uganda, associated with "
            "Baganda traditions and stories. Visitors can explore the natural "
            "surroundings and learn about its cultural significance."
        ),
        "title": "Discover Sezibwa Falls",
        "experience_slug": "discover-sezibwa-falls",
        "summary": "Explore the waterfall and learn about the cultural traditions associated with Sezibwa.",
    },
    {
        "name": "Amabere ga Nyina Mwiru",
        "slug": "amabere-ga-nyina-mwiru",
        "description": (
            "A limestone cave and rock formation site near Fort Portal, "
            "associated with a traditional Batoro story. Visitors can explore "
            "the formations and learn about the local legend."
        ),
        "title": "Explore the Amabere Caves",
        "experience_slug": "explore-amabere-caves",
        "summary": "Discover the limestone formations and Batoro legend associated with Amabere ga Nyina Mwiru.",
    },
    {
        "name": "Ziwa Rhino Sanctuary",
        "slug": "ziwa-rhino-sanctuary",
        "description": (
            "A conservation area in Uganda associated with the protection and "
            "reintroduction of rhinoceroses. Visitors can learn about rhino "
            "conservation and available guided tracking experiences."
        ),
        "title": "Discover Rhino Conservation",
        "experience_slug": "discover-rhino-conservation",
        "summary": "Learn about rhino conservation and the sanctuary's work through an available guided experience.",
    },
]


def import_catalogue() -> None:
    db = SessionLocal()

    created_destinations = 0
    updated_destinations = 0
    created_experiences = 0
    updated_experiences = 0

    try:
        for item in DESTINATIONS:
            destination = db.scalar(
                select(Destination).where(
                    Destination.slug == item["slug"]
                )
            )

            if destination is None:
                destination = Destination(
                    name=item["name"],
                    slug=item["slug"],
                    description=item["description"],
                    country="Uganda",
                    status="draft",
                    verification_status="pending_review",
                    source_urls=[],
                )
                db.add(destination)
                db.flush()
                created_destinations += 1
            else:
                destination.name = item["name"]
                destination.description = item["description"]
                destination.country = "Uganda"
                destination.status = "draft"
                destination.verification_status = "pending_review"
                destination.source_urls = []
                updated_destinations += 1

            experience = db.scalar(
                select(Experience).where(
                    Experience.slug == item["experience_slug"]
                )
            )

            if experience is None:
                experience = Experience(
                    destination_id=destination.id,
                    title=item["title"],
                    slug=item["experience_slug"],
                    summary=item["summary"],
                    status="draft",
                    verification_status="pending_review",
                    source_urls=[],
                    sort_order=0,
                )
                db.add(experience)
                created_experiences += 1
            else:
                experience.destination_id = destination.id
                experience.title = item["title"]
                experience.summary = item["summary"]
                experience.status = "draft"
                experience.verification_status = "pending_review"
                experience.source_urls = []
                updated_experiences += 1

        db.commit()

        print("\nUGANDA CATALOGUE IMPORT COMPLETE")
        print("--------------------------------")
        print(f"Destinations created: {created_destinations}")
        print(f"Destinations updated: {updated_destinations}")
        print(f"Experiences created:  {created_experiences}")
        print(f"Experiences updated:  {updated_experiences}")
        print(f"Total destinations:   {len(DESTINATIONS)}")
        print(f"Total experiences:    {len(DESTINATIONS)}")
        print("\nAll imported records are drafts pending review.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    import_catalogue()
